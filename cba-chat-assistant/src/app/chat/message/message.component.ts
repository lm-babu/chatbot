import { Component, input } from '@angular/core';
import { Message } from '../../shared/models/message.model';

@Component({
  selector: 'app-message',
  standalone: true,
  templateUrl: './message.component.html',
  styleUrl: './message.component.scss'
})
export class MessageComponent {
  message = input.required<Message>();
}
